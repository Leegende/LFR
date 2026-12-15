Includes = {
	"constants.fxh"
	"standardfuncsgfx.fxh"
	"pdxmap.fxh"
	"shadow.fxh"
	"tiled_pointlights.fxh"
	"fow.fxh"
}

PixelShader =
{
	Samplers =
	{
		HeightTexture =
		{
			Index = 0
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		LeanTexture1 =
		{
			Index = 1
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		LeanTexture2 =
		{
			Index = 2
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		ProvinceSecondaryColorMap =
		{
			Index = 3
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		SpecularMap =
		{
			Index = 4
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		WaterRefraction =
		{
			Index = 5
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Clamp"
			AddressV = "Clamp"
		}
		IceDiffuse =
		{
			Index = 6
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		IceNoise =
		{
			Index = 7
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		ReflectionCubeMap =
		{
			Index = 8
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Clamp"
			AddressV = "Clamp"
			Type = "Cube"
		}
		SnowMudTexture =
		{
			Index = 9
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		LightIndexMap =
		{
			Index = 10
			MagFilter = "Point"
			MinFilter = "Point"
			MipFilter = "Point"
			AddressU = "Clamp"
			AddressV = "Clamp"
		}
		LightDataMap =
		{
			Index = 11
			MagFilter = "Point"
			MinFilter = "Point"
			MipFilter = "Point"
			AddressU = "Clamp"
			AddressV = "Clamp"
		}
		GradientBorderChannel1 =
		{
			Index = 12
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Clamp"
			AddressV = "Clamp"
		}
		GradientBorderChannel2 =
		{
			Index = 13
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Clamp"
			AddressV = "Clamp"
		}
		ShadowMap =
		{
			Index = 15
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
			Type = "Shadow"
		}
	}
}


VertexStruct VS_INPUT_WATER
{
    int2 position			: POSITION;
};

VertexStruct VS_OUTPUT_WATER
{
    float4 position			: PDX_POSITION;
	float3 pos				: TEXCOORD0; 
	float2 uv				: TEXCOORD1;
	float4 screen_pos		: TEXCOORD2; 
	float3 cubeRotation     : TEXCOORD3;
	float4 vShadowProj      : TEXCOORD4;	
	float4 vScreenCoord		: TEXCOORD5;
	float2 uv_ice			: TEXCOORD6;	
};


ConstantBuffer( 3, 48 )
{
	float3 vTime_HalfPixelOffset;
};



VertexShader =
{
	MainCode VertexShader
	[[
		VS_OUTPUT_WATER main( const VS_INPUT_WATER VertexIn )
		{
			VS_OUTPUT_WATER VertexOut;
			VertexOut.pos = float3( VertexIn.position.x, WATER_HEIGHT, VertexIn.position.y );
			VertexOut.position = mul( ViewProjectionMatrix, float4( VertexOut.pos.x, VertexOut.pos.y, VertexOut.pos.z, 1.0f ) );
			VertexOut.screen_pos = VertexOut.position;
			VertexOut.screen_pos.y = FIX_FLIPPED_UV( VertexOut.screen_pos.y );
			VertexOut.uv = float2( ( VertexIn.position.x + 0.5f ) / MAP_SIZE_X,  ( VertexIn.position.y + 0.5f - MAP_SIZE_Y ) / -MAP_SIZE_Y );
			VertexOut.uv *= float2( MAP_POW2_X, MAP_POW2_Y ); //POW2
			VertexOut.uv_ice = VertexOut.uv * float2( MAP_SIZE_X, MAP_SIZE_Y ) * 0.1f;
			VertexOut.uv_ice *= float2( FOW_POW2_X, FOW_POW2_Y ); //POW2
		
			float vAnimTime = vTime_HalfPixelOffset.x * 0.01f;
			VertexOut.cubeRotation = normalize( float3( sin( vAnimTime ) * 0.5f, sin( vAnimTime ), cos( vAnimTime ) * 0.3f ) );
			
			VertexOut.vShadowProj = mul( ShadowMapTextureMatrix, float4( VertexOut.pos, 1.0f ) );	
			
			VertexOut.vScreenCoord.x = ( VertexOut.position.x * 0.5 + VertexOut.position.w * 0.5 );
			VertexOut.vScreenCoord.y = ( VertexOut.position.w * 0.5 - VertexOut.position.y * 0.5 );
			VertexOut.vScreenCoord.z = VertexOut.position.w;
			VertexOut.vScreenCoord.w = VertexOut.position.w;	
			
			return VertexOut;
		}
		
		
		
	]]
}

PixelShader =
{
	MainCode PixelShader
	[[
		float IceHash( float2 p )
		{
			p = frac( p * float2( 123.34f, 456.21f ) );
			p += dot( p, p + 45.32f );
			return frac( p.x * p.y );
		}

		float2 IceHash2( float2 p )
		{
			float3 p3 = frac( float3( p.xyx ) * float3( 0.1031f, 0.1030f, 0.0973f ) );
			p3 += dot( p3, p3.yzx + 33.33f );
			return frac( ( p3.xx + p3.yz ) * p3.zy );
		}

		float IceNoise2D( float2 p )
		{
			float2 i = floor( p );
			float2 f = frac( p );
			float2 u = f * f * ( 3.0f - 2.0f * f );
			float a = IceHash( i );
			float b = IceHash( i + float2( 1.0f, 0.0f ) );
			float c = IceHash( i + float2( 0.0f, 1.0f ) );
			float d = IceHash( i + float2( 1.0f, 1.0f ) );
			return lerp( lerp( a, b, u.x ), lerp( c, d, u.x ), u.y );
		}

		float IceFBM( float2 p )
		{
			float v = 0.0f;
			float a = 0.5f;
			v += a * IceNoise2D( p ); p *= 2.03f; a *= 0.5f;
			v += a * IceNoise2D( p ); p *= 2.01f; a *= 0.5f;
			v += a * IceNoise2D( p );
			return v;
		}

		// Returns crack mask (1.0 on crack lines, 0.0 inside ice plates)
		float IceCracks( float2 p )
		{
			// 2D domain warp curves straight Voronoi segments into organic ice leads
			float2 warp = float2(
				IceFBM( p * 0.85f + float2( 3.1f, 7.4f ) ),
				IceFBM( p * 0.85f + float2( 11.7f, 2.9f ) )
			) - 0.5f;
			p += warp * 0.90f;

			float2 n = floor( p );
			float2 f = frac( p );
			float md1 = 8.0f;
			float md2 = 8.0f;
			for ( int j = -1; j <= 1; j++ )
			{
				for ( int i = -1; i <= 1; i++ )
				{
					float2 g = float2( float( i ), float( j ) );
					float2 o = IceHash2( n + g );
					float2 r = g + o - f;
					float d = dot( r, r );
					if ( d < md1 )
					{
						md2 = md1;
						md1 = d;
					}
					else if ( d < md2 )
					{
						md2 = d;
					}
				}
			}
			float edgeDist = sqrt( md2 ) - sqrt( md1 );
			return 1.0f - smoothstep( 0.015f, 0.135f, edgeDist );
		}

		float SampleWaterHeightSmooth( float2 uv, float2 uvTexel )
		{
			float2 d = uvTexel * 0.65f;
			float c  = tex2D( HeightTexture, uv ).x * 4.0f;
			float e  = (
				tex2D( HeightTexture, uv + float2(  d.x, 0.0f ) ).x +
				tex2D( HeightTexture, uv + float2( -d.x, 0.0f ) ).x +
				tex2D( HeightTexture, uv + float2( 0.0f,  d.y ) ).x +
				tex2D( HeightTexture, uv + float2( 0.0f, -d.y ) ).x
			) * 2.0f;
			float k  = (
				tex2D( HeightTexture, uv + float2(  d.x,  d.y ) ).x +
				tex2D( HeightTexture, uv + float2( -d.x,  d.y ) ).x +
				tex2D( HeightTexture, uv + float2(  d.x, -d.y ) ).x +
				tex2D( HeightTexture, uv + float2( -d.x, -d.y ) ).x
			);
			return ( c + e + k ) * 0.0625f;
		}

		float SampleShoreRing( float2 uv, float2 uvTexel, float r, float hScale )
		{
			float d = r * 0.7071f;
			float s = 0.0f;
			s += smoothstep( 0.955f, 0.995f, tex2D( HeightTexture, uv + float2(  r,  0.0f ) * uvTexel ).x * hScale );
			s += smoothstep( 0.955f, 0.995f, tex2D( HeightTexture, uv + float2( -r,  0.0f ) * uvTexel ).x * hScale );
			s += smoothstep( 0.955f, 0.995f, tex2D( HeightTexture, uv + float2(  0.0f,  r ) * uvTexel ).x * hScale );
			s += smoothstep( 0.955f, 0.995f, tex2D( HeightTexture, uv + float2(  0.0f, -r ) * uvTexel ).x * hScale );
			s += smoothstep( 0.955f, 0.995f, tex2D( HeightTexture, uv + float2(  d,  d ) * uvTexel ).x * hScale );
			s += smoothstep( 0.955f, 0.995f, tex2D( HeightTexture, uv + float2( -d,  d ) * uvTexel ).x * hScale );
			s += smoothstep( 0.955f, 0.995f, tex2D( HeightTexture, uv + float2(  d, -d ) * uvTexel ).x * hScale );
			s += smoothstep( 0.955f, 0.995f, tex2D( HeightTexture, uv + float2( -d, -d ) * uvTexel ).x * hScale );
			return s * 0.125f;
		}

		float SampleDirLand( float2 uv, float2 dir, float2 uvTexel, float hScale )
		{
			float hNear = tex2D( HeightTexture, uv + dir * 16.0f * uvTexel ).x * hScale;
			float hFar  = tex2D( HeightTexture, uv + dir * 40.0f * uvTexel ).x * hScale;
			return smoothstep( 0.955f, 0.995f, max( hNear, hFar ) );
		}

		float4 main( VS_OUTPUT_WATER Input ) : PDX_COLOR
		{
			float2 uvTexel = float2( MAP_POW2_X / MAP_SIZE_X, MAP_POW2_Y / MAP_SIZE_Y );
			float hScale = 255.0f / 95.6f;
			float waterHeight = SampleWaterHeightSmooth( Input.uv, uvTexel ) * hScale;
			float waterShore = smoothstep( 0.974f, 0.998f, waterHeight );

			float3 normal;
			SampleWaterNormal( Input.uv, vTime_HalfPixelOffset.x, normal, LeanTexture2 );

			float vSpecMap = tex2D( SpecularMap, Input.uv ).a;
			normal.y += ( 1.0f - vSpecMap );
			normal.xz *= vSpecMap;
			normal = SafeNormalize3( normal, float3( 0.0f, 1.0f, 0.0f ) );

			float3 vGlobeNormal = CalcGlobeNormal( Input.pos.xz );
			float vNightFactor = DayNightFactor( vGlobeNormal );
			float3 SunDirWater = CalculateSunDirectionWater( Input.pos, vGlobeNormal );

			float safeW = ( abs( Input.screen_pos.w ) > 1e-6f ) ? Input.screen_pos.w : 1e-6f;
			float2 refractiveUV = ( Input.screen_pos.xy / safeW ) * 0.5f + 0.5f;
			refractiveUV.y = 1.0f - refractiveUV.y;
			refractiveUV += vTime_HalfPixelOffset.gb;
			float vRefractionScale = saturate( 5.0f - ( Input.screen_pos.z / safeW ) * 5.0f );

			float2 vRefractionDistortion = normal.xz * vRefractionScale * 1.80f;

			float3 vEyeDir = SafeNormalize3( Input.pos - vCamPos.xyz, float3( 0.0f, -1.0f, 0.0f ) );
			float3 reflection = reflect( vEyeDir, normal );

			float vSpecularIntensity = 0.000f;
			float vGlossiness = 0; 

			float3 reflectiveColor = texCUBE( ReflectionCubeMap, reflection ).rgb;

			float3 refrSample = tex2D( WaterRefraction, refractiveUV.xy - vRefractionDistortion ).rgb;//underwater structure
			float hasRefr = step( 0.0005f, dot( refrSample, refrSample ) );

			float fresnelBias = 0.24f; // CUBEMAP INTENSITY
			float fresnel = saturate( dot( -vEyeDir, normal ) ) * 0.5f;
			float fresnelInv = 1.0f - fresnel;
			float fresnelInv2 = fresnelInv * fresnelInv;
			float fresnelInv4 = fresnelInv2 * fresnelInv2;
			fresnel = saturate( fresnelBias + ( 1.0f - fresnelBias ) * ( fresnelInv4 * fresnelInv4 * fresnelInv2 ) );
			float3 refractiveColor = lerp( reflectiveColor, ( refrSample * 0.80f ) * ( 1.0f - fresnel ) + reflectiveColor * fresnel, hasRefr );

			// Winter lake whitening & detailed coastal ice (8-way radial smoothing to avoid blocky corners)
			float vSnowCenter = GetSnow( GetMudSnowColorRaw( Input.pos, SnowMudTexture ) );
			float vSnowRing = (
				GetSnow( GetMudSnowColorRaw( Input.pos + float3(  20.0f, 0.0f,   0.0f ), SnowMudTexture ) ) +
				GetSnow( GetMudSnowColorRaw( Input.pos + float3( -20.0f, 0.0f,   0.0f ), SnowMudTexture ) ) +
				GetSnow( GetMudSnowColorRaw( Input.pos + float3(   0.0f, 0.0f,  20.0f ), SnowMudTexture ) ) +
				GetSnow( GetMudSnowColorRaw( Input.pos + float3(   0.0f, 0.0f, -20.0f ), SnowMudTexture ) ) +
				GetSnow( GetMudSnowColorRaw( Input.pos + float3(  14.1f, 0.0f,  14.1f ), SnowMudTexture ) ) +
				GetSnow( GetMudSnowColorRaw( Input.pos + float3( -14.1f, 0.0f,  14.1f ), SnowMudTexture ) ) +
				GetSnow( GetMudSnowColorRaw( Input.pos + float3(  14.1f, 0.0f, -14.1f ), SnowMudTexture ) ) +
				GetSnow( GetMudSnowColorRaw( Input.pos + float3( -14.1f, 0.0f, -14.1f ), SnowMudTexture ) )
			) * 0.125f;
			float vWinter = smoothstep( 0.06f, 0.48f, lerp( vSnowCenter, max( vSnowCenter, vSnowRing ), 0.65f ) );

			float vIceFade = 0.0f;
			if ( vWinter > 0.001f )
			{
				// Smooth 3-ring radial coast proximity (rounds off blocky pixel corners)
				float shoreRing1 = SampleShoreRing( Input.uv, uvTexel, 2.5f, hScale );
				float shoreRing2 = SampleShoreRing( Input.uv, uvTexel, 6.0f, hScale );
				float shoreRing3 = SampleShoreRing( Input.uv, uvTexel, 11.0f, hScale );

				float vShoreSelf = smoothstep( 0.960f, 0.995f, waterHeight );
				float vShoreProximity = saturate( vShoreSelf * 0.30f + shoreRing1 * 0.45f + shoreRing2 * 0.35f + shoreRing3 * 0.25f );

				// Isotropic 8-direction enclosed lake detection (cardinals + diagonals)
				float landR  = SampleDirLand( Input.uv, float2(  1.0f,   0.0f ),   uvTexel, hScale );
				float landL  = SampleDirLand( Input.uv, float2( -1.0f,   0.0f ),   uvTexel, hScale );
				float landU  = SampleDirLand( Input.uv, float2(  0.0f,   1.0f ),   uvTexel, hScale );
				float landD  = SampleDirLand( Input.uv, float2(  0.0f,  -1.0f ),   uvTexel, hScale );
				float landNE = SampleDirLand( Input.uv, float2(  0.7071f,  0.7071f ), uvTexel, hScale );
				float landSW = SampleDirLand( Input.uv, float2( -0.7071f, -0.7071f ), uvTexel, hScale );
				float landNW = SampleDirLand( Input.uv, float2( -0.7071f,  0.7071f ), uvTexel, hScale );
				float landSE = SampleDirLand( Input.uv, float2(  0.7071f, -0.7071f ), uvTexel, hScale );

				float vLakePairs = ( min( landL, landR ) + min( landU, landD ) + min( landNE, landSW ) + min( landNW, landSE ) ) * 0.25f;
				float vLakeSurrounded = saturate( ( landR + landL + landU + landD + landNE + landSW + landNW + landSE - 3.5f ) * 0.35f );
				float vLakeMask = smoothstep( 0.15f, 0.75f, max( vLakePairs * 1.4f, vLakeSurrounded ) );

				// High-detail procedural ice + IceDiffuse normal map
				float4 vIceDiffuse = tex2D( IceDiffuse, Input.uv_ice * 1.6f );
				float vFbmCoarse = IceFBM( Input.pos.xz * 0.14f );
				float vFbmFine = IceFBM( Input.pos.xz * 0.55f + float2( 17.3f, 9.1f ) );
				float vCracksLarge = IceCracks( Input.pos.xz * 0.16f );
				float vCracksSmall = IceCracks( Input.pos.xz * 0.45f + float2( 7.2f, 4.8f ) );
				float vCrackMask = saturate( vCracksLarge * 0.75f + vCracksSmall * 0.35f );

				// Organic pack-ice coast edge (broken up by multi-octave fBm & rounded by radial proximity)
				float vCoastField = vShoreProximity - ( 1.0f - vFbmCoarse ) * 0.38f - ( 1.0f - vFbmFine ) * 0.14f;
				float vCoastEdge = smoothstep( 0.08f, 0.48f, vCoastField ) * vWinter;
				// Smoothly anchor near-shore band using blurred ring rather than raw heightmap texels
				vCoastEdge = max( vCoastEdge, smoothstep( 0.35f, 0.85f, shoreRing1 * 0.75f + vShoreSelf * 0.25f ) * vWinter * 0.90f );

				// Lakes freeze across their surface with subtle thin-ice / crack variation
				float vLakeThickness = saturate( 0.65f + vFbmCoarse * 0.30f + vFbmFine * 0.15f - vCracksLarge * 0.22f );
				float vLakeFreeze = vLakeMask * vWinter * vLakeThickness;

				vIceFade = saturate( max( vCoastEdge, vLakeFreeze ) );

				// Combine IceDiffuse normal map with procedural crack ridge normal
				float3 vIceNormal = SafeNormalize3( vIceDiffuse.rbg - 0.5f, float3( 0.0f, 1.0f, 0.0f ) );
				vIceNormal.xz *= 1.6f;
				vIceNormal = SafeNormalize3( vIceNormal, float3( 0.0f, 1.0f, 0.0f ) );
				normal = SafeNormalize3( lerp( normal, vIceNormal, vIceFade * 0.85f ), normal );

				// HDR-calibrated ice colors (ComposeLightCached multiplies by HdrRange, so keep diffuse ~0.18..0.48)
				float3 vDeepIce = float3( 0.14f, 0.26f, 0.39f );
				float3 vPlateIce = float3( 0.28f, 0.38f, 0.48f );
				float3 vFrostSnow = float3( 0.43f, 0.49f, 0.56f );

				float vFrostFactor = saturate( vFbmCoarse * 0.7f + vFbmFine * 0.5f - 0.15f );
				float3 vCoastIceColor = lerp( vDeepIce, vPlateIce, saturate( vShoreProximity * 0.7f + vFrostFactor * 0.4f ) );
				float3 vLakeIceColor = lerp( vPlateIce, vFrostSnow, saturate( 0.35f + vFrostFactor * 0.65f ) );
				float3 vBaseIceColor = lerp( vCoastIceColor, vLakeIceColor, vLakeMask );

				// Soften crack darkening so leads blend naturally with ice plates
				vBaseIceColor = lerp( vBaseIceColor, vDeepIce * 0.72f, vCrackMask * 0.45f );
				float vNormalRim = saturate( dot( vIceNormal, float3( 0.4f, 0.85f, 0.3f ) ) );
				vBaseIceColor *= lerp( 0.84f, 1.12f, vNormalRim );

				// Let a hint of underlying water show through thin coastal/cracked ice
				float vOpacity = saturate( vIceFade * ( 0.78f + 0.22f * vFrostFactor - vCrackMask * 0.20f ) );
				refractiveColor = lerp( refractiveColor, vBaseIceColor, vOpacity );
				vRefractionDistortion *= ( 1.0f - vIceFade );
				vSpecularIntensity += vIceFade * ( 0.035f + 0.03f * ( 1.0f - vFrostFactor ) );
				vGlossiness += vIceFade * 8.0f;
			}

			float vBloomAlpha = 0.0f;

			gradient_border_apply( refractiveColor, normal, 
				Input.uv + vRefractionDistortion * 0.002f,
				GradientBorderChannel1, GradientBorderChannel2, 0.0f, 
				vGBCamDistOverride_GBOutlineCutoff.zw * GB_OUTLINE_CUTOFF_SEA,
				vGBCamDistOverride_GBOutlineCutoff.xy, vBloomAlpha );
			secondary_color_mask( refractiveColor, normal, 
				Input.uv - vRefractionDistortion * 0.001, 
				ProvinceSecondaryColorMap, 
				vBloomAlpha );

			LightingProperties lightingProperties;
			lightingProperties._WorldSpacePos = Input.pos;
			lightingProperties._ToCameraDir = -vEyeDir;
			lightingProperties._Normal = normal;
			lightingProperties._Diffuse = refractiveColor;
			lightingProperties._Glossiness = vGlossiness;
			lightingProperties._SpecularColor = vec3(vSpecularIntensity);
			lightingProperties._NonLinearGlossiness = 1.0f;

			float3 diffuseLight = vec3(0.0);
			float3 specularLight = vec3(0.0);

			float fShadowTerm = 1.0f;

			CalculateSunLightDirCached( lightingProperties, fShadowTerm, SunDirWater, vNightFactor, diffuseLight, specularLight );

			float3 vOut = ComposeLightCached(lightingProperties, diffuseLight, specularLight, vNightFactor);
			vOut = DayNightWithBlendCached( vOut, vNightFactor, lerp(BORDER_NIGHT_DESATURATION_MAX, 1.0f, vBloomAlpha) );

			float hasRefl = step( 0.00001f, dot( reflectiveColor, reflectiveColor ) );
			float vWaterAlpha = lerp( fresnel * hasRefl, 1.0f, hasRefr ) * ( 1.0f - waterShore );
			return float4( vOut, vWaterAlpha );
		}
	]]
}


BlendState BlendState
{
	BlendEnable = yes
	AlphaTest = no
	SourceBlend = "src_alpha"
	DestBlend = "inv_src_alpha"
	WriteMask = "RED|GREEN|BLUE"
}

Effect water_low_gfx
{
	VertexShader = "VertexShader"
	PixelShader = "PixelShader"
}

Effect water_no_refractions
{
	VertexShader = "VertexShader"
	PixelShader = "PixelShader"
}

Effect water
{
	VertexShader = "VertexShader"
	PixelShader = "PixelShader"
}
