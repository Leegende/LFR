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
		float3 ApplyIce( float3 vColor, float2 vPos, inout float3 vNormal, float4 vMudSnowColor, float2 vIceUV, out float vIceFade )
		{
			float4 vIceDiffuse = tex2D( IceDiffuse, vIceUV );
			float vIceNoise = tex2D( IceNoise, ( vPos + 0.5f ) * ICE_NOISE_TILING ).r;
		
			float vSnow = saturate( GetSnow( vMudSnowColor ) - 0.0f );
			

			vIceFade = vSnow * 1.0f;
			vIceFade *= vIceNoise;

			float vOpacity = 1 - cam_distance( ICE_CAM_MIN, ICE_CAM_MAX );
			vIceFade *= vOpacity;

			float vMapLimitFade = saturate( saturate( (vPos.y/MAP_SIZE_Y) - 0.74f )*800.0f );
			vIceFade *= vMapLimitFade;
			
			vIceFade = saturate( ( vIceFade-0.3f ) * 10.0f );
			float3 vIceNormal = SafeNormalize3( vIceDiffuse.rbg - 0.5f, float3( 0.0f, 1.0f, 0.0f ) );
			vNormal = SafeNormalize3( lerp( vNormal, vIceNormal, vIceFade ), float3( 0.0f, 1.0f, 0.0f ) );
		
			float3 vIceColor = ICE_COLOR * vIceDiffuse.a;
			vColor = lerp( vColor, vIceColor, vIceFade );
		
			return vColor;
		}
		float MultiSampleTexX( in sampler2D TexCh, in float2 vUV )
		{
			float vOffsetX = -0.5f / MAP_SIZE_X;
			float vOffsetY = -0.5f / MAP_SIZE_Y;
			float vResult = tex2D( TexCh, vUV ).x;
			vResult += tex2D( TexCh, vUV + float2( -vOffsetX, 0 ) ).x;
			vResult += tex2D( TexCh, vUV + float2( 0, -vOffsetY ) ).x;
			vResult += tex2D( TexCh, vUV + float2( vOffsetX, 0 ) ).x;
			vResult += tex2D( TexCh, vUV + float2( 0, vOffsetY ) ).x;
			vResult += tex2D( TexCh, vUV + float2( -vOffsetX, -vOffsetY ) ).x;
			vResult += tex2D( TexCh, vUV + float2(  vOffsetX, -vOffsetY ) ).x;
			vResult += tex2D( TexCh, vUV + float2(  vOffsetX,  vOffsetY ) ).x;
			vResult += tex2D( TexCh, vUV + float2( -vOffsetX,  vOffsetY ) ).x;
			vResult /= 9;
			return vResult;
		}
		
		float4 main( VS_OUTPUT_WATER Input ) : PDX_COLOR
		{
			float waterHeight = tex2D( HeightTexture, Input.uv ).x * ( 255.0f / 95.6f );
			float waterShore = smoothstep( 0.972f, 0.996f, waterHeight );

			float2 B;
			float3 M;
			float3 normal;
			SampleWater( Input.uv, vTime_HalfPixelOffset.x, B, M, normal, LeanTexture1, LeanTexture2 );

			float vSpecMap = tex2D( SpecularMap, Input.uv ).a;
			normal.y += ( 1.0f - vSpecMap );
			normal.xz *= vSpecMap;
			normal = SafeNormalize3( normal, float3( 0.0f, 1.0f, 0.0f ) );

			float vFlatten = vSpecMap;
			B *= vFlatten;
			M *= vFlatten * vFlatten;

			float3 vGlobeNormal = CalcGlobeNormal( Input.pos.xz );
			float vNightFactor = DayNightFactor( vGlobeNormal );
			float3 SunDirWater = CalculateSunDirectionWater( Input.pos, vGlobeNormal );

			float3 vToCamDir = SafeNormalize3( vCamPos.xyz - Input.pos, float3( 0.0f, 1.0f, 0.0f ) );
			float3 Hraw = vToCamDir.xzy + -SunDirWater.xzy;
			float Hlen2 = dot( Hraw, Hraw );
			float3 H = ( Hlen2 > 1e-8f ) ? ( Hraw * rsqrt( Hlen2 ) ) : float3( 0.0f, 0.0f, 1.0f );
			float Hz = ( abs( H.z ) > 1e-4f ) ? H.z : 1e-4f;
			float2 HWave = H.xy / Hz - B;

			float3 sigma = M - float3( B * B, B.x * B.y );
			float det = sigma.x * sigma.y - sigma.z * sigma.z;
			float e = HWave.x * HWave.x * sigma.y + HWave.y * HWave.y * sigma.x - 2.0f * HWave.x * HWave.y * sigma.z;
			float spec = ( det <= 1e-6f ) ? 0.0f : min( exp( -0.5f * max( e, 0.0f ) / det ) / sqrt( det ), 6.0f );

			float safeW = ( abs( Input.screen_pos.w ) > 1e-6f ) ? Input.screen_pos.w : 1e-6f;
			float2 refractiveUV = ( Input.screen_pos.xy / safeW ) * 0.5f + 0.5f;
			refractiveUV.y = 1.0f - refractiveUV.y;
			refractiveUV += vTime_HalfPixelOffset.gb;
			float vRefractionScale = saturate( 5.0f - ( Input.screen_pos.z / safeW ) * 5.0f );

			float2 vRefractionDistortion = normal.xz * vRefractionScale * 1.80f;

			float3 vEyeDir = -vToCamDir;
			float3 reflection = reflect( vEyeDir, normal );

			float vSpecularIntensity = lerp( 0.018f, 0.060f, saturate( spec * 0.35f ) ) * saturate( 1.0f - waterShore * 0.5f );
			float vGlossiness = lerp( 14.0f, 52.0f, saturate( spec * 0.25f ) ) * ( 0.35f + 0.65f * vSpecMap );

			float3 reflectiveColor = texCUBE( ReflectionCubeMap, reflection ).rgb * 1.15f;

			float vShallow = smoothstep( 0.62f, 0.965f, waterHeight );
			float3 fallbackColor = lerp( float3( 0.024f, 0.064f, 0.140f ), float3( 0.062f, 0.210f, 0.285f ), vShallow );

			float3 refrSample = tex2D( WaterRefraction, refractiveUV.xy - vRefractionDistortion ).rgb;//underwater structure
			float3 refractiveColor = ( dot( refrSample, refrSample ) < 0.0005f )
				? fallbackColor
				: ( refrSample * lerp( float3( 0.88f, 0.96f, 1.06f ), float3( 1.04f, 1.14f, 1.10f ), vShallow ) );

			float fresnelBias = 0.22f; // Balanced Fresnel so deep oceans & coastal shallows stay rich
			float fresnel = saturate( dot( -vEyeDir, normal ) ) * 0.65f;
			float fresnelInv = 1.0f - fresnel;
			float fresnelInv2 = fresnelInv * fresnelInv;
			float fresnelInv4 = fresnelInv2 * fresnelInv2;
			fresnel = saturate( fresnelBias + ( 1.0f - fresnelBias ) * ( fresnelInv4 * fresnelInv4 * fresnelInv2 ) );
			refractiveColor = refractiveColor * ( 1.0f - fresnel ) + reflectiveColor * fresnel;

			float vIceFade = 0.0f;
			float4 vMudSnowColor = GetMudSnowColor( Input.pos, SnowMudTexture );
			refractiveColor = ApplyIce( refractiveColor, Input.pos.xz, normal, vMudSnowColor, Input.uv_ice, vIceFade );
			vRefractionDistortion *= 1.0f - vIceFade;
			vSpecularIntensity += vIceFade * 0.04f;
			vGlossiness += vIceFade * 16.0f;

			// Subtle coastal surf foam near beaches & islands
			float vCoastBand = smoothstep( 0.950f, 0.985f, waterHeight ) * ( 1.0f - smoothstep( 0.988f, 0.998f, waterHeight ) );
			float vFoamRipple = saturate( 0.55f + ( normal.x + normal.z ) * 1.4f );
			float vCoastFoam = vCoastBand * vFoamRipple * ( 1.0f - vIceFade );
			refractiveColor = lerp( refractiveColor, float3( 0.58f, 0.72f, 0.78f ), vCoastFoam * 0.35f );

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
			lightingProperties._ToCameraDir = vToCamDir;
			lightingProperties._Normal = normal;
			lightingProperties._Diffuse = refractiveColor;
			lightingProperties._Glossiness = vGlossiness;
			lightingProperties._SpecularColor = vec3(vSpecularIntensity);
			lightingProperties._NonLinearGlossiness = 1.0f;

			float3 diffuseLight = vec3(0.0);
			float3 specularLight = vec3(0.0);

			float4 vShadowFOW = tex2Dproj( ShadowMap, Input.vScreenCoord );
			float vShadowValue = saturate( vShadowFOW.r + ( 1.0f - ShadowFadeFactor ) );
			float fShadowTerm = ( 1.0f - SHADOW_WEIGHT_WATER ) + SHADOW_WEIGHT_WATER * vShadowValue;

			CalculateSunLightDirCached( lightingProperties, fShadowTerm, SunDirWater, vNightFactor, diffuseLight, specularLight );

			float3 vOut = ComposeLightCached(lightingProperties, diffuseLight, specularLight, vNightFactor);
			vOut = ApplyFOWSampled( vOut, vShadowFOW );
			vOut = DayNightWithBlendCached( vOut, vNightFactor, lerp(BORDER_NIGHT_DESATURATION_MAX, 1.0f, vBloomAlpha) );
			vOut = saturate( vOut );
			vOut = lerp( vOut, vOut * vOut * ( 3.0f - 2.0f * vOut ), 0.10f );

			return float4( vOut, 1.0f - waterShore );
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
